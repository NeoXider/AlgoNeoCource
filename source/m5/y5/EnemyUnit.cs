using UnityEngine;

namespace Lessons.M5.Y5
{
    public class EnemyUnit : MonoBehaviour
    {
        public int maxHealth = 3;
        public float moveSpeed = 1.2f;
        public int wallDamage = 1;
        public int reward = 2;

        private int currentHealth;

        // Вызывается один раз при появлении врага
        void Start()
        {
            currentHealth = maxHealth;
        }

        // Вызывается каждый кадр
        void Update()
        {
            // Идём вниз, к стене
            transform.position += Vector3.down * moveSpeed * Time.deltaTime;
        }

        // Получает урон от стрелы
        public virtual void TakeDamage(int damage)
        {
            // Уже побеждённый враг урон не получает
            if (currentHealth <= 0)
            {
                return;
            }

            currentHealth -= damage;

            if (currentHealth <= 0)
            {
                Die();
            }
        }

        // Гибель врага: награда и исчезновение
        protected virtual void Die()
        {
            // Кошелёк на сцене один — находим его и отдаём награду
            Wallet wallet = FindAnyObjectByType<Wallet>();
            wallet.AddCoins(reward);

            Destroy(gameObject);
        }

        // Вызывается, когда враг коснулся другого коллайдера
        void OnTriggerEnter2D(Collider2D other)
        {
            DefensePoint wall = other.GetComponent<DefensePoint>();

            // Это не стена — идём дальше
            if (wall == null)
            {
                return;
            }

            wall.TakeDamage(wallDamage);
            Destroy(gameObject);
        }
    }
}
